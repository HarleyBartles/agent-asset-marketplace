# Execution Lane Override

Use when the execution skill you are in differs from the `Execution Strategy` written in the plan.

## Authority order

When picking an execution lane, follow this order:

1. **Human explicit direction.** The human partner told you which skill to use, or explicitly chose a lane. This wins over all other signals.
2. **The human-approved plan lane.** The `Execution Strategy` recorded after plan review is the operative recommendation for this plan.
3. **Your own assessment of the plan.** Use this only when neither the human nor the approved plan settles the lane.

## One-lane rule

Choose from execution cost as well as task shape. Native execution preserves one inline integration context and adds one fresh whole-branch review; subagent-driven execution spends fresh implementer and reviewer contexts on every task plus the final review. Tightly coupled sequential work normally favors Native; genuinely independent tasks can justify the additional SDD review cost.

Pick one lane before execution starts. Announce it:

> "I am using `<lane-name>` to execute this plan."

Then see it through. Do not switch lanes mid-execution unless the human asks you to.

## When the plan recommends a different lane

If the plan's `Execution Strategy` does not match the lane you are about to use, stop long enough to identify the authority for the mismatch:

- human direction: name it and proceed;
- approved plan lane: follow it unless the human changed direction later;
- no settled lane: make a defensible assessment from the plan, record it in the execution ledger and final report, and proceed.

Do not silently override an approved plan lane because the template or the active skill names a different default.
