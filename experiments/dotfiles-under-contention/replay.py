"""Offline exercises, not a deployment utility. Python 3.11+, Git and chezmoi."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib


def check(ok, why):
    if not ok:
        raise RuntimeError(why)


def run_lab(root):
    tools = {name: shutil.which(name) for name in ('git', 'chezmoi')}
    check(all(tools.values()), 'Git and chezmoi must be installed and on PATH')
    # Never pass through Git path overrides, author identities or chezmoi settings.
    env = {k: v for k, v in os.environ.items()
           if k.upper() in {'PATH', 'SYSTEMROOT', 'WINDIR', 'COMSPEC', 'PATHEXT', 'SYSTEMDRIVE'}}
    sandbox = root / 'sandbox'
    sandbox.mkdir()
    for key in ('HOME', 'USERPROFILE', 'APPDATA', 'LOCALAPPDATA', 'XDG_CONFIG_HOME',
                'XDG_CACHE_HOME', 'XDG_DATA_HOME', 'TMP', 'TEMP', 'TMPDIR'):
        env[key] = str(sandbox)
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='file', LC_ALL='C')

    def run(tool, *args, cwd=root, code=0):
        p = subprocess.run([tools[tool], *args], cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                           capture_output=True, timeout=20)
        check(p.returncode == code, f'{tool} {args[0]}: exit {p.returncode}, expected {code}: '
              + p.stderr[:250].decode(errors='replace'))
        return p.stdout

    print(run('git', '--version').decode().strip())
    print(run('chezmoi', '--version').decode().strip())
    source, live = root / 'source', root / 'live'
    source.mkdir(); live.mkdir()
    config = root / 'empty.toml'
    config.write_bytes(b'')

    def cm(*args):
        return run('chezmoi', '-c', config, '-S', source, '-D', live, '--cache', root/'cache',
                   '--persistent-state', root/'state.db', '--no-tty', '--no-pager', *args)

    a, b = source/'settings.txt', live/'settings.txt'
    a.write_bytes(b'base\n'); cm('apply')
    check(b.read_bytes() == b'base\n', 'wrong destination')
    a.write_bytes(b'source change\n'); b.write_bytes(b'live change\n')
    check(cm('status').strip(), 'drift was not detected')
    cm('re-add', b); cm('verify')
    check(a.read_bytes() == b.read_bytes() == b'live change\n', 're-add semantics differ')
    print('REPRODUCED: verify passes after the uncommitted source change disappears')

    def merge(left, base, right, code=0):
        originals = [left, base, right]
        files = [root/name for name in ('left', 'base', 'right')]
        for f, data in zip(files, originals):
            f.write_bytes(data)
        result = run('git', 'merge-file', '-p', '--diff3', '-L', 'proposal', '-L', 'base',
                     '-L', 'live', *files, code=code)
        check([f.read_bytes() for f in files] == originals, 'an input changed')
        return result

    conflict = merge(b'mode = a\n', b'mode = old\n', b'mode = b\n', code=1)
    check(all(x in conflict for x in (b'<<<<<<< proposal', b'||||||| base', b'>>>>>>> live',
                                      b'mode = a', b'mode = old', b'mode = b')), 'missing version')
    print('PASS: overlapping edits give a reviewable conflict; all three originals survive')

    def sample(low, high):
        return f'minimum = {low}\n# Worker pool\nunit = "jobs"\n# Upper bound\nmaximum = {high}\n'.encode()

    def valid(data):
        x = tomllib.loads(data.decode())
        return 0 <= x['minimum'] <= x['maximum']

    base, left, right = sample(1, 10), sample(8, 10), sample(1, 4)
    check(all(valid(x) for x in (base, left, right)), 'a proposal was already broken')
    bad = merge(left, base, right)
    check(bad == sample(8, 4) and not valid(bad), 'expected an invalid clean merge')
    good = merge(sample(3, 10), base, right)
    check(good == sample(3, 4) and valid(good), 'valid control failed')
    print('PASS: clean TOML merges distinguish invalid 8..4 from valid 3..4')

    # A local bare repository exercises real push rules without a network or account.
    remote = root/'local.git'
    run('git', 'init', '-q', '--bare', '-b', 'main', remote)
    first, second = root/'author A', root/'author B'
    run('git', 'init', '-q', '-b', 'main', first)

    def git(cwd, *args, code=0):
        return run('git', '-c', 'user.name=Example', '-c', 'user.email=test@example.invalid',
                   '-c', 'core.autocrlf=false', *args, cwd=cwd, code=code).strip()

    def save(cwd, data, label):
        (cwd/'pool.toml').write_bytes(data)
        git(cwd, 'add', 'pool.toml'); git(cwd, 'commit', '-qm', label)
        return git(cwd, 'rev-parse', 'HEAD')

    start = save(first, base, 'base')
    git(first, 'push', remote, 'HEAD:main')
    git(first, 'worktree', 'add', '-q', '-b', 'proposal-b', second, 'HEAD')
    one = save(first, left, 'raise minimum')
    check(git(second, 'rev-parse', 'HEAD') == start and not git(second, 'status', '--porcelain'),
          'worktree isolation failed')
    two = save(second, right, 'lower maximum')
    git(first, 'push', remote, 'HEAD:main')
    git(second, 'push', remote, 'HEAD:main', code=1)
    check(git(remote, 'rev-parse', 'main') == one and git(second, 'rev-parse', 'HEAD') == two,
          'stale push overwrote or discarded a proposal')
    print('PASS: second non-fast-forward push refused; both commits still available')
    tree = git(first, 'merge-tree', '--write-tree', 'main', 'proposal-b').decode('ascii')
    check(git(first, 'show', tree+':pool.toml') == bad.strip(), 'preview result differs')
    print('PASS: merge-tree previews the same invalid result before changing either checkout')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='dotfiles trial ') as directory:
        run_lab(Path(directory).resolve())
