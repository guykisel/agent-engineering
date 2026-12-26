# Resume the old job or issue a new one?

A worker has permission to install package 217 on a test device. It gets delayed. You pause the job, then give one of two instructions:

- **Resume:** “Continue the original install.”
- **Reissue:** “Discard the original request. Start a new install of 217.”

By the time the worker returns, the device accepts work and the package number is 217 in both cases. **Should the delayed worker still be allowed to act?** Only on resume. The package identifies what to install, not which request you meant to keep.

## What the destination accepted

The [experiment](destination.py) starts a worker process, waits for it to read permission, and holds it there. A controller process records a pause and exits. A replacement controller reads that saved state, applies the next instruction and exits. Only then can the old worker submit. In the unchanged control both controllers leave the job alone.

The destination is a temporary SQLite database. Accepting work means inserting a row, not installing software. Each cell reports whether an **old** request produced a row. Read across the last two rows before choosing a check.

| Instruction | Use earlier permission | Check enabled now | Also match package | Also match instruction generation |
| --- | --- | --- | --- | --- |
| Leave 217 alone | Yes | Yes | Yes | Yes |
| Keep 217 paused | Yes | No | No | No |
| Replace with 218 | Yes | Yes | No | No |
| Resume 217 | Yes | Yes | Yes | Yes |
| Discard and reissue 217 | Yes | Yes | Yes | No |

On replacement and reissue, the test also submits the fresh request. All four checks accept it. With package matching alone, the reissue case accepts **two distinct requests for 217**. Deduplicating by request ID would still let both through.

## What changed between resume and reissue?

The controller keeps an instruction number, called a *generation*. Resume leaves it at 1. Replacement and reissue advance it to 2. The worker carries the number it read before the pause. It must not silently adopt the current number when retrying.

The strongest check compares the worker's original package and generation to the current enabled instruction in the same SQL statement that records acceptance. [SQLite serializes writes](https://www.sqlite.org/isolation.html). A separate read followed by an unconditional write leaves another opportunity for the instruction to change.

Mike Burrows describes a related choice in [The Chubby lock service for loosely-coupled distributed systems, §2.4](https://research.google.com/archive/chubby-osdi06.pdf). A server can reject a delayed request using a lock sequencer. For systems that couldn't readily add that check, Chubby offered a delay to reduce the risk. Waiting longer isn't proof that an old worker has disappeared. Here the number identifies an instruction, not a lock or a person's authority.

## Reproduce the comparison

From the repository root with Python 3.11+ and its standard SQLite module:

```text
python -I -B -S experiments/paused-retry/destination.py
```

The script prints runtime versions and 20 JSON lines, one per fresh database. `goal` contains enabled, package and generation. `accepted` lists request label, package and generation. The script checks the pause on restart, verifies nothing started before release and compares the actual rows with the expected ones. Process events control the order; timeouts bound waits, not the result.

Windows runs with CPython 3.12.9 / SQLite 3.45.3 and CPython 3.13.18 / SQLite 3.55.0 produced identical case records. These are forced sequences, not failure rates. The restart is an orderly process replacement, not a power failure. The exercise trusts its writers, uses one device and does not test malicious callers, duplicated delivery or rollback of an already accepted action.

For an agent, ask whether a delayed worker should still publish after a person replaces a request with another one targeting the same file. A row in a local database cannot enforce that decision at a separate publishing service. Check what that service can reject before promising a safe pause.

[Back to the unanswered question](README.md)
