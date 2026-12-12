# EDN-021: When to show forecast errors on the dashboard

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M6
- **Activity / Topic:** Comparing forecasts as readings arrive (#83)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I compared our model with a simple forecast that repeats the previous 48
readings. For a fair comparison, I only scored the two predictions for a given
half-hour once the actual demand for that half-hour was available.

## Rationale

The file already contains the demand for the whole period. If I used those
values as soon as the model made a prediction, I could calculate tomorrow's
error today.

## AI Involvement

I discussed when to hide a score with Codex. It wrote the calculations and the
code that updates the graphs, then caught and corrected a labelling error in
the combined results. *(Alternative assessment, solution generation and
other)*

## Response to AI

I set a minimum of 30 observations for each score, both for a state as a whole
and for each half-hour ahead. I also chose to hide the scores if we go five
minutes without an update. Otherwise an old result could look current. *(Used
as input for further analysis)*

## Assessment of the AI Contribution

When we stopped updating the results, the graphs went blank. They came back
with the next update. I picked 30 to avoid showing an average based on just a
few readings, although that's still too little to judge performance over a
full year.

## Other Evidence

[Scoring method](../forecast-quality.md) and
[PR #92](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/92). We used
training data to scale the errors. Across 150 forecasts, the 80% interval covered
61.25% to 74.93% of readings by state. We tested the dashboard locally. We still need
to try it on Virtech.
