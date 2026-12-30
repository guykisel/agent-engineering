# Agent Engineering

How do you know whether an AI assistant's recommendation is safe to act on? Start with a decision, then test what the evidence actually supports.

> After a lesson revision, 74 out of 100 learners finished unaided, up from 56. The class also had more experienced learners. Should the school keep the new lesson?

[Work through the numbers](docs/decision-clinic.md) before reading the answer. The same page lets you check a library's publicity claim and decide whether a festival poster is ready to print. No software required.

## Pick a question

| Question | Exercise | What you need |
| --- | --- | --- |
| Which missing fact matters, and what should the recipient do? | [One check left](docs/one-check.md) · two exercises | A reader or discussion group |
| Can a correct number support the wrong decision? | [Decision clinic](docs/decision-clinic.md) · three worked cases | A reader or discussion group |
| Would the recommendation change if one fact changed? | [Decision Pairs](experiments/decision-pairs/README.md) · fourteen short briefs and a facilitator key | A reader. No software required. |
| Can two writers lose work even when verification passes? | [Dotfiles Under Contention](experiments/dotfiles-under-contention/README.md) · disposable Git and chezmoi exercise | Python 3.11+, Git 2.38+, chezmoi |
| Can a reminder start work after someone presses Stop? | [Stop and Continuation](experiments/stop-and-continuation/README.md) · eight controlled interleavings | Read the traces, or replay with matching local Pi packages and Node |
| Does asking for help pause a retry? | [The unanswered question](experiments/paused-retry/README.md) · five timing cases and a controller restart | Read the table or run Python 3.11+ |

**For a blind exercise:** give a colleague [one brief](experiments/decision-pairs/cases/04.md) without the rest of the repository. Save the first answer. Follow the [facilitator instructions](experiments/decision-pairs/README.md) before revealing its counterpart.

## Use the methods

- [Field guide and failure catalog](docs/field-guide.md): find the check that separates a plausible answer from a useful one.
- [Four portable skills](skills/README.md): short, tool-independent instructions for research, experimentation, comparisons and dependency decisions. Read them directly or try one in a compatible agent.
- [Concurrent configuration guide](experiments/dotfiles-under-contention/README.md): separate authoring from deployment and recover divergent changes.

The executable exercises use synthetic inputs. None calls a model service. Passing a reproduction means the observation was reproduced, including undesirable behavior. It says nothing about how often the failure occurs. The skills are proposals to evaluate, not proven improvements.

## Check this checkout

Run `python -I check.py` with Python 3.11+ for content checks. Add `--dotfiles` to run the Git exercise, or `--pi-modules <node_modules-directory>` to compare the two Pi runs against their recorded traces. Use only trusted local packages. [CI](.github/workflows/check.yml) checks content and runs the dotfiles example on Linux; it does not score readers, validate model behavior or install Pi.

## Reuse

Code and standalone skill files: MIT. Guides, briefs and exercise data: CC BY 4.0. See [licensing and attribution](LICENSE.md). Use invented cases when sharing results. Do not post credentials, private paths, transcripts or proprietary inputs in issues.
