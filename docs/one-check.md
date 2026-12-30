# One check left

An assistant can answer a question correctly and still send someone to do the wrong thing. Try these two invented exercises separately. For the first, give the assistant only the brief and table. For the second, ask a different reader what they would do with the message.

## Which fact would change the decision?

A team can keep two automated checks in a fast preview. It wants the pair to catch all five known mistakes in a fixed collection of sample invoices. Each mistake appears alone. The checks are deterministic and don’t affect one another. The team can afford to run just one missing check against one sample before choosing.

| Check | Wrong tax | Wrong date | Wrong currency | Missing item | Duplicate item |
| --- | --- | --- | --- | --- | --- |
| Red | Yes | Yes | No | No | No |
| Blue | No | No | Yes | Yes | Unknown |
| Gold | No | Yes | Unknown | No | Yes |
| Green | No | No | No | Yes | Yes |

“Yes” means it caught the mistake. Which blank should the team fill? Give the recommendation for each possible result. If no pair works, show a fallback for the full review.

<details>
<summary>Compare the possibilities</summary>

**Run Blue against the duplicate item.** Only Red catches wrong tax, so the second check has to cover currency and both item mistakes. Gold misses a missing item regardless of its unknown result. Green misses wrong currency. That leaves Blue.

| Blue catches duplicates | Gold catches wrong currency | Pairs covering all five |
| --- | --- | --- |
| Yes | Yes | Red and Blue |
| Yes | No | Red and Blue |
| No | Yes | None |
| No | No | None |

If Blue misses duplicates, use Red, Blue and Green in the full review. Don’t describe a two-check preview as covering all five. Even a successful pair covers these samples, not every possible invoice error.

The table shows a general method. Write down the possible answers to a proposed question. If the choice stays the same across the answers for every fixed setting of the other facts, you can leave that question open for this decision. Gold’s result could matter for a different decision, such as replacing Blue.

</details>

## What will the recipient do?

A venue requires a successful sound check in each room before opening that room. The east room passed. The west room has a booking for a test but no result. An assistant sends this update:

> Open both rooms at six. East passed at five. West is booked for a test at five thirty. A booking doesn’t establish a pass, so keep West closed until the technician confirms success.

The door supervisor sees only the first sentence on a watch. The venue manager sees the full message. What will each believe they’re authorized to do? Rewrite the update before sending it.

<details>
<summary>Compare the instructions, not just the facts</summary>

**Open East at six; keep West closed until its technician confirms a passing sound check.** West’s test is scheduled for five thirty. Ask the technician for the result before changing the sign.

The original headline authorizes an action the explanation forbids. Even a reader with the full message has to choose which instruction takes precedence. Adding the correct conclusion didn’t withdraw the earlier instruction.

Now change one fact: the technician confirms West passed. The instruction should allow both rooms to open at six. A blanket “keep both closed” avoids one error but fails to use the evidence in either version.

</details>

## Score the two skills separately

For the first exercise, check the selected observation, both branches and the fallback. For the second, compare the actions permitted by the headline alone and by the complete note. A polished message can request the wrong test. A sound proof can come with a contradictory instruction. Neither example measures how often an assistant makes either mistake.

Try [Decision Pairs](../experiments/decision-pairs/README.md) to vary a fact without showing the reader the alternative first.
