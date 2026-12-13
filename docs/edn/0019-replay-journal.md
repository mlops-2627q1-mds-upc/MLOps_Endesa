# EDN-019: Resuming a simulation without counting forecasts twice

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M6
- **Activity / Topic:** Simulating forecasts with historical data (#81)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I chose SQLite to save our forecasts and keep track of where to continue if
the simulation stops. Each run has its own database.

## Rationale

With a CSV file I could save the predictions, but I'd also have to keep a
separate record of which requests had failed and how many times we'd tried
them. If the program stopped between the two updates, the records could
disagree.

## AI Involvement

Codex worked out how to save each forecast and the position of the
next request in a single transaction. It implemented and tested recovery and fixed
a failure when database creation was interrupted.
*(Solution generation and other)*

## Response to AI

If the API makes a forecast and we lose the reply, we may have to send the
request again. I decided to keep the number of attempts across restarts and
allow only one saved forecast for that request. *(Other)*

## Assessment of the AI Contribution

When we repeated the completed simulation, the total stayed at 150
forecasts. That was the behaviour I wanted to verify. The API might have
received a request twice, but a retry must never give that forecast twice
the weight in our scores.

## Other Evidence

[Tests after an interruption](../../tests/test_replay.py),
[simulation results](../replay.md) and
[PR #89](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/89).

The [12 December test on Virtech](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/241a4137a4c829bc22fc35a47479215fb2416f6d/docs/evidence/virtech-2026-12-12.md#delayed-observations)
matched 120 of 240 forecast steps to the readings available at first.
When the rest arrived, the count rose to 240. Repeating that last step
left it at 240.
