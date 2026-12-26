# Does asking for help pause a retry?

An agent loses contact with a test device. A retry is due. You receive one message:

> Should I retry the install?

You close your laptop without answering. Can another install start?

**The message alone tells you nothing about the retry.** Even an empty queue can mean the timer hasn't fired yet, a worker has already taken the job, or the job was successfully withdrawn.

## Move the question one step at a time

A timer puts a retry on a queue. A worker claims it. The device accepts the request and starts work. Later the install finishes. Ask the same question at each of the five boundaries, with no reply. In a second pass restart the controller immediately after it asks. Leave the timer, queue, worker and device intact.

For the three boundaries **before the device starts**, count new starts after the question:

| Controller action before asking | No restart | With restart |
| --- | ---: | ---: |
| Send the message only | 3 of 3 | 3 of 3 |
| Remove the retry if it is in the queue | 2 of 3 | 2 of 3 |
| Block new starts in controller memory | 0 of 3 | 3 of 3 |
| Save the block but check it only when the worker claims the job | 1 of 3 | 1 of 3 |
| Save the block and enforce it when the device accepts work | 0 of 3 | 0 of 3 |

Withdrawal worked only between enqueue and claim. A saved block survives restart, but a worker that already received permission can still act on its old answer. Compare the last two rows: the only difference is **when permission is checked**.

The other two boundaries matter just as much. Ask **after acceptance but before completion**, and the install finishes after the question under all five policies. Ask **after completion**, and the install is already done. Neither case calls for another attempt just because nobody replied.

## What should the person hear?

Compare two messages, each appropriate only when the corresponding state has been verified:

- **Retry blocked.** The device won't accept this retry while we wait. The first request's outcome is still unknown. No action needed now.
- **Retry already accepted.** The install may finish. I blocked further attempts and will check the result before proposing another.

The model covers the retry only. It does not resolve the original request or implement monitoring. If the device cannot confirm acceptance, say what is unknown. Don't tell someone they can safely walk away based on a queue snapshot.

[Google's incident response guidance](https://sre.google/sre-book/managing-incidents/#clear-live-handoff) asks for explicit acceptance before transferring command. That doesn't mean every agent update needs a reply. If the operation can wait safely, leave it waiting. If it can't, use the agreed escalation process rather than assuming the recipient took over.

## Reproduce or challenge the result

From the repository root:

```text
python -I experiments/paused-retry/replay.py
python -I experiments/paused-retry/replay.py --traces
```

The [script](replay.py) checks 50 traces: five policies, five positions and two restart conditions. `cut` counts steps before the question, starting at zero. Five additional controls omit the question and require one successful install each. An implementation that simply disables all work fails those controls.

This is a deterministic model, not a device test or a failure rate. It assumes a single retry, a reliable saved flag, and, for the last row, a permission check inseparable from accepting work. If a worker can check permission, wait, and then start using its earlier answer, the last row need not hold. To test a real system safely, hold a fake worker just after that check, pause, then release it. Observe whether the destination accepts anything, not just whether the controller reports success.

**Next:** [Resume the old job or issue a new one?](restart.md) holds a worker across controller replacement and checks what a SQLite destination accepted.

Compare [a controlled runtime example of a late reminder](../stop-and-continuation/README.md) and [the timed-out install exercise](https://guykisel.github.io/game-production-engineering/practice/takeover/).
