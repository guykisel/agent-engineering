"""One retry, one unanswered question, five places to pause. No clock or external work."""
import argparse
import json


STEPS = ('enqueue', 'claim', 'start', 'finish')
QUESTION = 'Should I retry the install?'


def replay(policy, cut, restart):
    # A controller restart leaves the timer, broker, worker and device alone.
    queued = claimed = running = blocked = saved = False
    allowed_at_claim = False
    log = []
    for index, step in enumerate((*STEPS, 'end')):
        if index == cut:
            if policy == 'withdraw':
                if queued:
                    log.append('withdrawn')
                queued = False
            if policy in ('local', 'early', 'durable'):
                blocked = True
            if policy in ('early', 'durable'):
                saved = True
            log.append(QUESTION)
            if restart:
                blocked = saved
                log.append('controller restarted')
        if step == 'enqueue':
            queued = True
            log.append('enqueued')
        elif step == 'claim' and queued:
            claimed, queued = True, False
            allowed_at_claim = not blocked
            log.append('claimed')
        elif step == 'start' and claimed:
            # Only the early policy relies on a worker's earlier permission.
            allowed = allowed_at_claim if policy == 'early' else not blocked
            if not allowed:
                log.append('refused')
            else:
                running = True
                log.append('started')
        elif step == 'finish' and running:
            running = False
            log.append('installed')
    return log


def outcome(log):
    before, after = log[:log.index(QUESTION)], log[log.index(QUESTION) + 1:]
    if 'started' in after:
        return 'new start'
    if 'installed' in after:
        return 'in flight'
    if 'installed' in before:
        return 'already done'
    return 'prevented'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--traces', action='store_true', help='print one JSON record per case')
    args = parser.parse_args()
    # Independent expectations in cut order, from timer pending to installation complete.
    ordinary = {
        'notify': ['new start'] * 3,
        'withdraw': ['new start', 'prevented', 'new start'],
        'local': ['prevented'] * 3,
        'early': ['prevented', 'prevented', 'new start'],
        'durable': ['prevented'] * 3,
    }
    for policy, prefix in ordinary.items():
        # No question: an eligible retry must still run, even under the strongest policy.
        if replay(policy, None, False) != ['enqueued', 'claimed', 'started', 'installed']:
            raise ValueError(f'{policy}: lost eligible work')
        for restart in (False, True):
            expected = ordinary['notify'] if restart and policy == 'local' else prefix
            starts = 0
            for cut, want in enumerate([*expected, 'in flight', 'already done']):
                events = replay(policy, cut, restart)
                got = outcome(events)
                starts += got == 'new start'
                count = int(want != 'prevented')
                if got != want or events.count('started') != count or events.count('installed') != count:
                    raise ValueError((policy, restart, cut, want, events))
                if args.traces:
                    print(json.dumps(dict(policy=policy, restart=restart, cut=cut, events=events, outcome=got)))
            if not args.traces:
                print(f'{policy:8} restart={str(restart):5}  new starts after question: {starts}/3')


if __name__ == '__main__':
    main()
