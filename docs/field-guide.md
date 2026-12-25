# What would a passing check miss?

A check can report exactly what it measured and still support the wrong decision. Before acting on a pass, finish this sentence: **“This check could pass even if …”** Pick a plausible ending that would change what you do. Test that one first.

## Choose a check that fits the decision

If a recommendation depends on a summary, try [three cases from education, research and creative production](decision-clinic.md). If it depends on two changes working together, try the example below. Neither path requires running code.

## A worked example: two agents, one worker pool

The pool must satisfy `0 <= minimum <= maximum`. Its starting range is 1–10. One author wants eight workers always available; another wants to cap usage at four.

| Check | Result | What remains unknown |
| --- | --- | --- |
| Test each proposal against its base | 8–10 and 1–4 both work | Can both requirements hold at once? |
| Preview with `git merge-tree --write-tree` | Clean merge | Does the merged program accept the settings? |
| Parse the resulting TOML | Both integers present | Do they form a usable interval? |
| Check the combined invariant | 8 ≤ 4 is false | Which requirement should change? |

A 3–4 control passes the same invariant. That shows the check can accept a valid merge. It does **not** give an agent authority to reduce the requested minimum to three. Preserve both proposals, look for the governing capacity requirement, and escalate only if the choice is still unresolved. [Run the exercise](../experiments/dotfiles-under-contention/README.md).

## Failure catalog

| Failure | Misleading evidence | Discriminating check |
| --- | --- | --- |
| Lost edit | Source and destination now match | Compare each writer's saved change with the common base and the deployed result. [Reproduction](../experiments/dotfiles-under-contention/README.md) |
| Incompatible intentions | Independent tests and a clean merge | Evaluate a condition spanning both edits on the actual merged candidate. [Code](../experiments/dotfiles-under-contention/replay.py) |
| Late continuation | Nothing was queued when Stop returned | Hold the dispatch until after Stop, then release it without a fresh request. [Trace](../experiments/stop-and-continuation/boundary.jsonl) |
| Stale recommendation | A confident explanation fits the symptom | Change one decisive fact with the objective fixed. Does the first action change for the right reason? [Exercise](../experiments/decision-pairs/README.md) |
| Wrong unit of success | Fewer recorded failures | Count people who completed the task without assistance, not attempts. [Brief](../experiments/decision-pairs/cases/09.md) |

The first three rows describe reproducible mechanisms. The last two are invented decision exercises, not observed rates of agent failure.

## How far does a result travel?

- **Observation:** the [recorded traces](../experiments/stop-and-continuation/boundary.jsonl) show a late reminder reaching a scripted model in one runtime version. They do not show how often this happens in use.
- **Inference:** a queue that drops pending work may still admit a late request. Before applying this to another system, check whether it also invalidates outstanding requests.
- **Choice:** for an optional retry, prefer cancellation over surprise work. For a required receipt of an already completed payment, dropping the notification might be the error. Identify what the person actually stopped.

## Three operating principles

1. **Change the method without changing the claim.** An isolated rehearsal can prove a configuration works in a clean home. It cannot prove that a particular machine received it. Keep that distinction in the first sentence of the handoff.
2. **Protect the person's ability to intervene.** A reminder that has not yet entered a queue cannot be removed from that queue. Test interruptions on both sides of admission. A decision to resume also needs a current objective, authority and budget.
3. **Preserve evidence before reconciliation.** Keep both proposals and the actual deployed base before overwriting anything. Prefer another reversible observation to a repair that destroys the only counterexample.

## Further reading

- [Git merge-tree](https://git-scm.com/docs/git-merge-tree) describes the preview operation and exit codes. [Chezmoi re-add](https://www.chezmoi.io/reference/commands/re-add/) documents the direction of synchronization.
- [Principles of Mixed-Initiative User Interfaces](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/11/chi99horvitz.pdf) discusses the costs of acting at the wrong time. The Stop exercise tests one implementation detail, not the broader theory.
- [CRITIC](https://arxiv.org/abs/2305.11738) studies tool feedback for correcting model outputs. The examples here ask a complementary question: what if the tool's answer is right but the chosen check is insufficient?
