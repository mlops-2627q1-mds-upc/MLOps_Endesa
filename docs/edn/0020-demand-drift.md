# EDN-020: Should a change in demand trigger an alert?

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M6
- **Activity / Topic:** Detecting changes in demand (#82)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I decided to use the test to identify changes in demand worth looking into. I
wouldn't send an automatic alert every time it detects a change.

## Rationale

For each state, I compared six separate periods of eight weeks with the
pattern we learnt from the training data. That way, each observation only
counts once, although we have to wait eight weeks for the first result.

## AI Involvement

Codex helped me design and run the tests. We subtracted the usual weekly
pattern and compared how much demand varied and how far it was from that
pattern on average. Codex set up Alibi Detect separately because it needs an
older version of NumPy. *(Alternative assessment, solution generation and
other)*

## Response to AI

What made me cautious was that the test flagged 8 of the 30 comparisons before
we changed anything in the historical data. When we deliberately changed
demand, it took 8 to 16 weeks of data to detect the change. *(Used as input
for further analysis)*

## Assessment of the AI Contribution

I wanted to know whether the time of year could explain those eight alarms.
When we accounted for annual seasonality, the count actually went up to 11.
Some could reflect real changes in demand, but we still don't know whether our
forecasts got worse in those periods.

## Other Evidence

[Results by state](../drift.md) and
[PR #91](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/91). The separate
30-day simulation was too short for even one eight-week comparison.
