# EDN-020: Should a change in demand trigger an alert?

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M6
- **Activity / Topic:** Detecting changes in demand (#82)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I use a change in demand as a reason to investigate. I decided against
paging the team on that signal alone.

## Rationale

If a state's demand changes but our forecast follows it, there may be
nothing to fix. I wanted to see how often the detector reacted to the
original data and how quickly it caught changes we introduced ourselves.

## AI Involvement

I chose to compare six separate eight-week periods per state with a
reference from training. Codex worked out how to measure changes in level
and variability after removing the weekly pattern. It set up Alibi Detect
in a separate environment and implemented and ran the comparisons.
*(Solution generation and other)*

## Response to AI

With a synthetic series whose pattern we held constant, the detector
raised no alarms in 30 comparisons. On the original historical data it
raised eight. I couldn't call those eight false alarms because demand
may really have changed. I wanted to know how much the time of year
mattered. *(Used as input for further analysis)*

## Assessment of the AI Contribution

We repeated the comparison on the same windows, adjusting for a 52-week
cycle estimated from nine earlier years of training data. The count rose
from 8 to 11. That left the cause open. Even for the changes we deliberately
introduced, detection took 8 to 16 weeks. Before using these alarms to
alert the team, I'd want to know whether our forecasts got worse in
the same periods.

## Other Evidence

[Results by state](../drift.md), [seasonal comparison](../drift.md#annual-seasonality-check) and
[PR #91](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/91). The separate
30-day simulation was too short for even one eight-week comparison.
