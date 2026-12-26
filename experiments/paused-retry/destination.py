"""Force an old worker to submit after two controller processes have exited."""
import json
from multiprocessing import get_context
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory


# Exactly one test device. Acceptance is the insertion itself, not a later side effect.
ACCEPT = {
    'cached': 'INSERT INTO accepted VALUES (?, ?, ?)',
    'open': 'INSERT INTO accepted SELECT ?, ?, ? FROM goal WHERE enabled',
    'package': 'INSERT INTO accepted SELECT ?, ?, ? FROM goal WHERE enabled AND package = ?2',
    'generation': ('INSERT INTO accepted SELECT ?, ?, ? FROM goal '
                   'WHERE enabled AND package = ?2 AND generation = ?3'),
}
# Resume preserves the instruction. Reissue replaces it, even for the same package.
CASES = {
    'unchanged': ((1, 217, 1), {'cached', 'open', 'package', 'generation'}),
    'resume': ((1, 217, 1), {'cached', 'open', 'package', 'generation'}),
    'paused': ((0, 217, 1), {'cached'}),
    'replace': ((1, 218, 2), {'cached', 'open'}),
    'reissue': ((1, 217, 2), {'cached', 'open', 'package'}),
}


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def current(db):
    return db.execute('SELECT enabled, package, generation FROM goal').fetchone()


def controller(path, case, restarted):
    db = sqlite3.connect(path, isolation_level=None, timeout=3)
    try:
        expected = (int(not restarted or case == 'unchanged'), 217, 1)
        require(current(db) == expected, 'wrong state on controller entry')
        if not restarted and case != 'unchanged':
            db.execute('UPDATE goal SET enabled = 0')
        if restarted and case == 'resume':
            db.execute('UPDATE goal SET enabled = 1')
        if restarted and case in ('replace', 'reissue'):
            package = 218 if case == 'replace' else 217
            db.execute('UPDATE goal SET enabled = 1, package = ?, generation = generation + 1',
                       (package,))
    finally:
        db.close()


def worker(path, policy, ready, release):
    db = sqlite3.connect(path, isolation_level=None, timeout=3)
    try:
        enabled, package, generation = current(db)
        require((enabled, package, generation) == (1, 217, 1), 'bad starting permission')
        ready.set()
        require(release.wait(30), 'worker timed out')
        db.execute(ACCEPT[policy], ('old', package, generation))
    finally:
        db.close()


def finish(process):
    process.join(10)
    if process.is_alive():
        process.kill()
        process.join(5)
        raise TimeoutError(process.name)
    require(process.exitcode == 0, (process.name, process.exitcode))


def trial(path, case, policy):
    ctx = get_context('spawn')
    ready, release = ctx.Event(), ctx.Event()
    db = sqlite3.connect(path, isolation_level=None, timeout=3)
    try:
        db.executescript('''
            CREATE TABLE goal(enabled INTEGER, package INTEGER, generation INTEGER);
            INSERT INTO goal VALUES (1, 217, 1);
            CREATE TABLE accepted(request TEXT PRIMARY KEY, package INTEGER, generation INTEGER);
        ''')
        pending = ctx.Process(target=worker, args=(path, policy, ready, release))
        pending.start()
        try:
            require(ready.wait(10), 'worker not ready')
            for restarted in (False, True):
                process = ctx.Process(target=controller, args=(path, case, restarted))
                process.start()
                finish(process)
            goal, allowed = CASES[case]
            require(current(db) == goal, 'wrong state after restart')
            require(db.execute('SELECT count(*) FROM accepted').fetchone() == (0,), 'early start')
            release.set()
            finish(pending)
        finally:
            if pending.is_alive():
                pending.kill()
                pending.join(5)

        expected = [('old', 217, 1)] if policy in allowed else []
        if goal[2] == 2:
            # Give the replacement its own valid request. Blocking everything must fail.
            db.execute(ACCEPT[policy], ('fresh', goal[1], goal[2]))
            expected.append(('fresh', goal[1], goal[2]))
        rows = db.execute('SELECT * FROM accepted ORDER BY rowid').fetchall()
        require(rows == expected, (case, policy, expected, rows))
        return {'case': case, 'policy': policy, 'goal': goal, 'accepted': rows}
    finally:
        db.close()


if __name__ == '__main__':
    print(json.dumps({'python': sys.version.split()[0], 'sqlite': sqlite3.sqlite_version}))
    for scenario in CASES:
        for rule in ACCEPT:
            with TemporaryDirectory() as folder:
                print(json.dumps(trial(Path(folder) / 'device.sqlite', scenario, rule)), flush=True)
