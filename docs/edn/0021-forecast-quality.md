# EDN-021: When to show forecast errors on the dashboard

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M6
- **Activity / Topic:** Comparing forecasts as readings arrive (#83)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I chose to compare our model with a forecast that repeats the previous
48 readings. I decided to score both forecasts for a given half-hour
only once the actual demand for that half-hour was available.

## Rationale

The file already contains the demand for the whole period. If I used those
values as soon as the model made a prediction, I could calculate tomorrow's
error today.

## AI Involvement

Codex implemented scoring, the dashboard and the code that updates it.
While testing the results it found and corrected a label that gave the
wrong forecast horizon for the combined score. *(Solution generation and
other)*

## Response to AI

I set a minimum of 30 observations for each score, both for a state as a whole
and for each half-hour ahead. I also chose to hide the scores if we go five
minutes without an update. Otherwise an old result could look current. *(Used
as input for further analysis)*

## Assessment of the AI Contribution

When updates stopped, the graphs went blank and then came back with the
next update. The Virtech replay showed why I also needed a sample count.
We matched all 240 readings, but each state had only one observation at
each forecast horizon. A score for the 48th half-hour in Tasmania would
have described a single prediction.

## Other Evidence

[Scoring method](../forecast-quality.md) and
[PR #92](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/92). We used
training data to scale the errors. Across 150 forecasts, the 80% interval covered
61.25% to 74.93% of readings by state.

The [12 December Virtech replay](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/241a4137a4c829bc22fc35a47479215fb2416f6d/docs/evidence/virtech-2026-12-12.md#delayed-observations)
matched all 48 steps in each of the five states. No state and horizon
pair reached 30 observations. We tested the forecast quality dashboard
locally and still need to check it on Virtech.
