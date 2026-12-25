# Agent Engineering

Practical exercises for people who build, use or supervise AI agents. Each starts with a result that sounds reassuring and asks what it actually proves.

> Two agents edit a worker pool. One raises the minimum from 1 to 8. The other lowers the maximum from 10 to 4. Both proposals pass their checks. Git merges them cleanly. How many workers can the pool run?

[Reproduce the merge](experiments/dotfiles-under-contention/README.md) or [read the field guide](docs/field-guide.md) for a way to catch it before deployment.

## Pick a question

| Question | Exercise | What you need |
| --- | --- | --- |
| Would the recommendation change if one fact changed? | [Decision Pairs](experiments/decision-pairs/README.md) · six short briefs and a facilitator key | A reader. No software required. |
| Can two writers lose work even when verification passes? | [Dotfiles Under Contention](experiments/dotfiles-under-contention/README.md) · disposable Git and chezmoi exercise | Python 3.11+, Git 2.38+, chezmoi |
| Can a reminder start work after someone presses Stop? | [Stop and Continuation](experiments/stop-and-continuation/README.md) · eight controlled interleavings | Read the traces, or replay with matching local Pi packages and Node |

**Start without installing anything:** give a colleague [one brief](experiments/decision-pairs/cases/04.md) without the rest of the repository. Save the first answer. Follow the [facilitator instructions](experiments/decision-pairs/README.md) before revealing its counterpart.

## Use the methods

- [Field guide and failure catalog](docs/field-guide.md): find the check that separates a plausible answer from a useful one.
- [Four portable skills](skills/README.md): short, tool-independent instructions for research, experimentation, comparisons and dependency decisions. Read them directly or try one in a compatible agent.
- [Concurrent configuration guide](experiments/dotfiles-under-contention/README.md): separate authoring from deployment and recover divergent changes.

The executable exercises use synthetic inputs. Neither calls a model service. Passing a reproduction means the observation was reproduced, including undesirable behavior. It says nothing about how often the failure occurs. The skills are proposals to evaluate, not proven improvements.

## Check this checkout

Run `python -I check.py` with Python 3.11+ for content checks. Add `--dotfiles` to run the Git exercise, or `--pi-modules <node_modules-directory>` to compare the two Pi runs against their recorded traces. Use only trusted local packages. [CI](.github/workflows/check.yml) checks content and runs the dotfiles example on Linux; it does not score readers, validate model behavior or install Pi.

## Reuse

Code and standalone skill files: MIT. Guides, briefs and exercise data: CC BY 4.0. See [licensing and attribution](LICENSE.md). Use invented cases when sharing results. Do not post credentials, private paths, transcripts or proprietary inputs in issues.
