---
name: controlled-experiment
description: Design or run a focused reproduction that distinguishes competing explanations. Use routine tests for a known requirement.
---

State two explanations and predict a result on which they disagree. Pick the smallest observable difference that matters. Set a stopping condition before running anything.

Use disposable inputs. Record the baseline and hold other factors steady. Confirm the intended intervention actually occurred. Include one case that should trigger the result and a close neighbor that should not. If both behave alike, check the measurement before judging the implementation.

For timing, verify equivalent outputs first. Separate cold and warm state, vary order and distinguish repeated measurements of one input from independent examples. For concurrency, control the order of events rather than hoping a sleep produces a race.

Keep the inputs, versions, method, failures and decisive observations. State which explanation is weakened, what remains plausible and whether another trial would change the decision. A forced ordering demonstrates possibility, not prevalence.
